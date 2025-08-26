from typing import Annotated

from fastapi import APIRouter, Depends, Header


router = APIRouter(prefix='/dep', tags=['Depends'])


async def get_x_foo_bar(foobar: Annotated[str, Header(alias='x-foo-bar')] = ''):
    return foobar


def get_header_dep(
    header_name: str,
    default_value: str = ''
):
    def dep(header: Annotated[str, Header(alias=header_name)] = default_value):
        return header
    
    return dep


@router.get('/single-direct-dependency')
async def single_direct_dependency(foobar: Annotated[str, Depends(get_x_foo_bar)]):
    return {
        'x-foobar': foobar,
        'message': 'ok'
    }
    
    
@router.get('multi-direct-and-via-func')
async def multi_direct_and_via_func(fizzbuzz: Annotated[str, Header(alias='x-fizz-buzz')],
                                    foobar: Annotated[str, Depends(get_x_foo_bar)]):
    return {
        'x-fizz-buzz': fizzbuzz,
        'x-foobar': foobar,
        'message': 'ok'
    }
    
    
@router.get('multi-indirect')
async def multi_indirect_dep(
    foobar: Annotated[str, Depends(get_header_dep('x-foobar'))],
    fizzbuzz: Annotated[str, Depends(get_header_dep('x-fizz-buzz', default_value='FizzBuzz'))]
):
    return {
        'x-foobar': foobar,
        'x-fizz-buzz': fizzbuzz,
        'message': 'ok'
    }